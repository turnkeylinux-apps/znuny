#!/usr/bin/perl
use strict;
use warnings;
use lib '/usr/share/otrs';
use Kernel::System::ObjectManager;

local $Kernel::OM = Kernel::System::ObjectManager->new();
my $addresses = $Kernel::OM->Get('Kernel::System::SystemAddress');
my %address = $addresses->SystemAddressGet(ID => 1);
die "Cannot read the initial Znuny system address\n" unless $address{ID};

if ($address{Name} ne 'znuny@localhost') {
    print "configured\n";
    exit 0;
}
if (!@ARGV) {
    print "default\n";
    exit 0;
}
die "Expected one support email address\n" unless @ARGV == 1;
my $email = $ARGV[0];
my $check = $Kernel::OM->Get('Kernel::System::CheckItem');
die "Znuny rejected the support email address: " . $check->CheckError() . "\n"
    unless $check->CheckEmail(Address => $email);
$address{Name} = $email;
die "Cannot update the Znuny system address\n"
    unless $addresses->SystemAddressUpdate(%address, UserID => 1);
print "configured\n";

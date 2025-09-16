#!/usr/bin/perl
##############################################################################
# Nombre Clase:  	Ordenes de Pago de Fondos ( OPFs)
# Ubicación:  		Tango
# Descripción:   	Administra las Ordenes de Pago de Fondos
#
# Version:        	1.00
# Fecha de Release: 27/02/2015
# Autor:       		Martha Quinteros
##############################################################################
package Tango::OPF;
use strict;

use Sys::Hostname;
use Ope::TipoCambio;
use Ope::Articulo;
use Std::Fecha;
use Std::Hora;
use Date::Simple('date','today','ymd');
use PDF::API2;
use PDF::Table;
use Number::Format;
use constant mm => 25.4 / 72;

my $curr_page_num=1;
my $pdf;
my $logo;
my $encabezado ; 

# Creación del objeto
sub new {
  my $class         = shift;
  my $conexion      = shift;
  my $id_sucursal   = shift;
  my $t_comp		= shift;
  my $n_comp		= shift;
  
  my $object = {};

  bless $object, $class;
  $object->setProperty( 'CONEXION', $conexion );

  if ( $id_sucursal  ne ""  and $t_comp ne "" and $n_comp ne "") {
    $object->getDatosOPF($id_sucursal, $t_comp, $n_comp);
  }
  else {
    ## No hago nada.
  }

  return $object;
}

sub getDatosOPF {

	my $object		= shift;
	my $id_sucursal	= shift;
	my $t_comp		= shift;
	my $n_comp		= shift;
	
	my $fechaaux = Std::Fecha->new();
	
	$object->setProperty('CANTLINES',   0 ); 
	
	my $sucursal_aux= Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);

	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" mov.COD_COMP, ";
	$queryst.=" mov.N_COMP, ";
	$queryst.= $fechaaux->getSqlServerSelect('mov.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.=" mov.COTIZACION	, ";
	$queryst.=" mov.TOTAL_IMPORTE_CTE, ";
	$queryst.=" mov.TOTAL_IMPORTE_EXT, ";
	$queryst.=" mov.CLASE, ";
	$queryst.=" mov.CONCEPTO, ";
	$queryst.=" mov.ID_SBA02 ";
	$queryst.="FROM " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablates_cabmov ." mov " ;
	$queryst.="WHERE 1 = 1 ";
	$queryst.=" AND mov.COD_COMP = '" . $t_comp . "' ";
	$queryst.=" AND mov.N_COMP = '" . $n_comp . "' ";
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos de la cabecera de la OPF
	#=======================================
	$object->setProperty('id_sucursal',			$id_sucursal );
	$object->setProperty('COD_COMP', 	  		$query_rec->{'COD_COMP'} );
	$object->setProperty('N_COMP', 				$query_rec->{'N_COMP'} );
	$object->setProperty('FECHA_EMIS', 			$query_rec->{'FECHA_EMIS'} );
	$object->setProperty('COTIZACION', 	  		$query_rec->{'COTIZACION'} );
	$object->setProperty('TOTAL_IMPORTE_CTE', 	$query_rec->{'TOTAL_IMPORTE_CTE'} );
	$object->setProperty('TOTAL_IMPORTE_EXT', 	$query_rec->{'TOTAL_IMPORTE_EXT'} );
	$object->setProperty('CLASE',  				$query_rec->{'CLASE'} );
	$object->setProperty('CONCEPTO',  			$query_rec->{'CONCEPTO'} );
	$object->setProperty('ID_SBA02',  			$query_rec->{'ID_SBA02'} );
	
	#=======================================
	# Completo el detalle
	#=======================================
	
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" det.CANT_MONE, ";
	$queryst.=" CAST ( det.COD_CTA as varchar(8) ) as COD_CTA, ";
	$queryst.=" itc.DESCRIPCIO desc_cuenta, ";
	$queryst.=" itc.MONEDA_EX moneda_cuenta, ";
	$queryst.= $fechaaux->getSqlServerSelect('det.FECHA', 'FECHA') . ", ";
	$queryst.=" det.COTIZ_MONE	, ";
	$queryst.=" det.D_H, ";
	$queryst.=" det.EFECTIVO, ";
	$queryst.=" det.MONTO, ";
	$queryst.=" det.RENGLON, ";
	$queryst.=" det.UNIDADES, ";
	$queryst.=" det.ID_SBA02, ";
	$queryst.=" det.ID_TIPO_COTIZACION ";
	$queryst.="FROM " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablates_detmov ." det , " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablates_cuentas ." itc " ;
	$queryst.="WHERE 1 = 1 ";
	$queryst.=" AND det.COD_CTA = itc.COD_CTA ";
	$queryst.=" AND det.COD_COMP = '" . $t_comp . "' ";
	$queryst.=" AND det.N_COMP = '" . $n_comp . "' ";
	$queryst.=" ORDER BY D_H ASC " ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('CONSULTA DE DETALLE MOVIMIENTO : ' . $queryst . " --- "  . '<br>');
	my $querycomp		= Std::Query->new($object->{'CONEXION'});
	$querycomp->querymultiple($queryst);
	my $arreglocomps	= $querycomp->getfilas();
	my $cantcomps   	= $querycomp->getcantfilas();
	
	for ( my $x_registro=0; $x_registro< $cantcomps; $x_registro++ ) {
							
		$object->addLine(
							  $arreglocomps->[$x_registro]{'CANT_MONE'} 
							, $arreglocomps->[$x_registro]{'COD_CTA'} 
							, $arreglocomps->[$x_registro]{'desc_cuenta'} 
							, $arreglocomps->[$x_registro]{'moneda_cuenta'} 							
							, $arreglocomps->[$x_registro]{'FECHA'} 
							, $arreglocomps->[$x_registro]{'COTIZ_MONE'} 
							, $arreglocomps->[$x_registro]{'D_H'} 
							, $arreglocomps->[$x_registro]{'EFECTIVO'} 
							, $arreglocomps->[$x_registro]{'MONTO'} 
							, $arreglocomps->[$x_registro]{'RENGLON'} 
							, $arreglocomps->[$x_registro]{'UNIDADES'} 
							, $arreglocomps->[$x_registro]{'ID_SBA02'} 
							, $arreglocomps->[$x_registro]{'ID_TIPO_COTIZACION'} 					
				)
							
	} # fin for movimientos.
	
	#=======================================
	# Completo si tiene movimientos con chequeras.
	#=======================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" CAST (cp.N_CHEQUE as INT) as N_CHEQUE, ";
	$queryst.=" cp.N_CHEQUERA , ";
	$queryst.=" cp.ID_BANCO, ";
	$queryst.=" b.desc_banco, ";
	$queryst.= $fechaaux->getSqlServerSelect('cp.FECHA_CHEQ', 'FECHA_CHEQ') . ", ";
	$queryst.=" cp.IMPORTE_CH ";
	$queryst.="FROM " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablates_cheques_propios ." cp, " . $sucursal_aux->getProperty('dblink') . 	$Tango::Config::tablates_bancos ." b " ;
	$queryst.=" WHERE 1 = 1 ";
	$queryst.=" AND cp.ID_BANCO = b.ID_BANCO ";
	$queryst.=" AND cp.T_COMP_EMI = '" . $t_comp . "' ";
	$queryst.=" AND cp.N_COMP_EMI = '" . $n_comp . "' ";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('CONSULTA DE DETALLE CHEQUES PROPIOS : ' . $queryst . " --- "  . '<br>');
	my $querycomp		= Std::Query->new($object->{'CONEXION'});
	$querycomp->querymultiple($queryst);
	my $arreglocheques	= $querycomp->getfilas();
	my $cant_cheques   	= $querycomp->getcantfilas();
	
	for ( my $x_registro=0; $x_registro< $cant_cheques; $x_registro++ ) {
							
		$object->addLineFondos(
							  $arreglocheques->[$x_registro]{'desc_banco'} 
							, $arreglocheques->[$x_registro]{'N_CHEQUERA'} 
							, $arreglocheques->[$x_registro]{'N_CHEQUE'} 
							, $arreglocheques->[$x_registro]{'FECHA_CHEQ'} 							
							, $arreglocheques->[$x_registro]{'IMPORTE_CH'} 
							
												
		)
							
	} # fin for cheques propios.
	

}

sub getProperty {
  my $object = shift;
  my $campo  = shift;

  return $object->{$campo};
}

sub setProperty {
  my $object = shift;
  my $campo  = shift;
  my $valor  = shift;
  
  $object->{$campo} = $valor;
  #if ( $campo eq 'FECHA_EMIS' ) {
    #en el caso de Fecha de Emision debo derivar la fecha Contable y Validar si la fecha
    #de emision es una fecha valida para el periodo contable de tango habilitado para ingreso de facturas
    # $Std::Config::debugging_digikol->ShowOnDebug('Seteo la fecha de emision ....' . $object->{$campo} . ' <br>');
    # (my $fecha_contable, my $fecha_factura) = $object->calculoFechaFactura($object->{$campo});
    # $object->{'FECHA_CONT'} = $fecha_contable->getFecha('DB');
    # $valor = $fecha_factura->getFecha('DB');
    # $object->{$campo} = $valor;
    
  #}
  return $object->{$campo};
}

sub getLineProperty {
  my $object = shift;
  my $campo  = shift;
  my $linea   = shift; 

  return $object->{$campo}->{$linea};
}

sub setLineProperty {
  my $object = shift;
  my $campo  = shift;
  my $linea   = shift; 
  my $valor  = shift;

  $object->{$campo}->{$linea} = $valor;
  return $object->{$campo}->{$linea};
}

sub getNextLine {
  my $object = shift; 
  
  $object->{'CANTLINES'}++;
  return $object->{'CANTLINES'};
}

sub getMaxLine {
    my $object = shift; 
  return $object->{'CANTLINES'};
}

sub addLine{
  my $object      		= shift;
  my $cant_mone    		= shift;
  my $cod_cta      		= shift;
  my $desc_cuenta  		= shift;
  my $moneda_cuenta		= shift;
  my $fecha    			= shift;
  my $cotiz_mone   		= shift;
  my $D_H      			= shift;
  my $efectivo      	= shift;
  my $monto      		= shift;
  my $renglon      		= shift;
  my $unidades			= shift;
  my $id_sba02   	 	= shift;
  my $id_tipo_cotizacion= shift;
  
  
	my $indice = $object->getNextLine(); 
	$Std::Config::debugging_digikol->ShowOnDebug('Indice en AddLine: Inserto la nueva info en la posicion ' . 
										$indice . ' <br>');

	# INSERTO LOS VALORES PARA  EL COMPROBANTE IMPUTADO EN LA POSCION QUE LE CORRESPONDE
	my $fecha 		= Std::Fecha->new($fecha );
	
	$object->setLineProperty('L_CANT_MONE',       	$indice, $cant_mone);
	$object->setLineProperty('L_COD_CTA',			$indice, $cod_cta);
	$object->setLineProperty('L_desc_cuenta',		$indice, $desc_cuenta);
	$object->setLineProperty('L_moneda_cuenta',		$indice, $moneda_cuenta);
	$object->setLineProperty('L_FECHA',   			$indice, $fecha->getFecha('DB')); ## Agregarle 
	$object->setLineProperty('L_COTIZ_MONE',		$indice, $cotiz_mone);
	$object->setLineProperty('L_D_H',				$indice, $D_H);
	$object->setLineProperty('L_EFECTIVO',			$indice, $efectivo);
	$object->setLineProperty('L_MONTO',   			$indice, $monto);
	$object->setLineProperty('L_RENGLON',   		$indice, $renglon);
    $object->setLineProperty('L_UNIDADES',   		$indice, $unidades);
    $object->setLineProperty('L_ID_SBA02',   		$indice, $id_sba02);
    $object->setLineProperty('L_ID_TIPO_COTIZACION',$indice, $id_tipo_cotizacion);
  	$Std::Config::debugging_digikol->ShowOnDebug('En AddLine: L_D_H: ' . 
										$object->getLineProperty('L_D_H',	$indice) . ' <br>');

}

sub getNextLineFon {
    my $object = shift; 
  $object->{'CANTLINESFON'}++;
  return $object->{'CANTLINESFON'};
}

sub getMaxLineFon {
    my $object = shift; 
  return $object->{'CANTLINESFON'};
}

sub addLineFondos{
  my $object      	= shift;
  my $desc_banco	= shift;
  my $chequera    	= shift;
  my $nro_cheque    = shift;
  my $fecha_cheque  = shift; 
  my $importe_ch	= shift;

   my $indice=$object->getNextLineFon();
  
  
  $object->setLineProperty('LFON_desc_banco'     , $indice, $desc_banco);
  $object->setLineProperty('LFON_CHEQUERA'       , $indice, $chequera);
  $object->setLineProperty('LFON_NRO_CHEQUE'     , $indice, $nro_cheque);
  $object->setLineProperty('LFON_FECHA_CHEQUE'   , $indice, $fecha_cheque);
  $object->setLineProperty('LFON_IMPORTE_CH' 	, $indice, $importe_ch);
  

}

sub getTipoCuenta (){
  my $object  = shift;
  my $cod_cuenta = shift;
  
  my $query      = Std::Query->new( $object->{'CONEXION'} );
  my $queryst="";
  $queryst.=" SELECT  itc.tipo tipo_cuenta,   itc.descripcio desc_cuenta" ;
  $queryst.="       , itc.id_banco, ibt.desc_banco" ;
  $queryst.="       , itc.moneda_ex  moneda" ;
  $queryst.=" FROM isa_tesoreria_cuentas itc ";
  $queryst.="   LEFT JOIN isa_bancos_tango ibt on itc.ID_BANCO = ibt.ID_BANCO";
  $queryst.=" WHERE itc.COD_CTA = '" . $cod_cuenta . "' ";
  
  $Std::Config::debugging_digikol->ShowOnDebug('getTipoCuenta : ' . $queryst . " --- "  . '<br>');
  my $reten_acum_rec       = $query->queryrecord($queryst);
  
  $Std::Config::debugging_digikol->ShowOnDebug('getTipoCuenta : ' 
                                            . ' desc_cuenta ' . $reten_acum_rec->{'desc_cuenta'} 
											. ' moneda '      . $reten_acum_rec->{'moneda'} 
											. " --- "  . '<br>');
  return ( $reten_acum_rec->{'tipo_cuenta'}
         , $reten_acum_rec->{'id_banco'}
         , $reten_acum_rec->{'desc_cuenta'}
         , $reten_acum_rec->{'desc_banco'}
         , $reten_acum_rec->{'moneda'}
         ) ; 
}

sub my_new_page_func {
	my $next_page = $pdf->page();
	$next_page->mediabox('A4');
	my $pdftable 	= new PDF::Table;

	my $encabezado ; 
	my $curr_page;
	my $pages_spanned;
	my $curr_start_y;
	my $font_size     = 10; 

	$$encabezado[2] = [''
	                 , ''
					 , 'Hoja: '
					 , $curr_page_num++];

     # Si se quiere el LOGO descomentar esta seccion
     my $photo = $next_page->gfx;
     ##die("No pudo abrir el archivo: $!") unless -e $logo;
     my $photo_file = $pdf->image_gif($logo);
     $photo->image( $photo_file, 125 / mm, 270 / mm, 50 / mm, 18 / mm );
     # FIN Si se quiere el LOGO descomentar esta seccion

    
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Tabla Encabezado  <br>');                         

    # build the table layout
    ($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $next_page,
         $encabezado,
         x => 50,
         -w => 495,
         start_y => 750, #795
         next_y  => 750,
         -start_h => 100,
         next_h  => 100,
         # some optional params
         -padding => 3,
         padding_right => 10,
		 # Con white no se ven las lineas
		 border_color => 'white',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => "#FFFFFF",
             font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
             font_size  => 14,
             #font_color => "#006600",
             repeat     => 1,
         },
         column_props => [
            {
                #min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                #min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
            {
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],
#           # etc.
         ],
    );
	return $next_page;
}

sub   pdfPrintEncabezadoOP {
       my $pdftable       = shift;
       my $pdf            = shift;
       my $page           = shift;
       my $encabezado     = shift; 
       my $logo           = shift;
       my $num_page   	  = shift;
	   my $id_sucursal	  = shift;
	   my $font_size     = 10; 
	   
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Agrego el logo  <br>');                         
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Numero PAGINA ' . $num_page.  '<br>' );

    # Si se quiere el LOGO descomentar esta seccion
    my $photo = $page->gfx;
    ##die("No pudo abrir el archivo: $!") unless -e $logo;
    my $photo_file = $pdf->image_gif($logo);
	if ($id_sucursal eq '1'){
		$photo->image( $photo_file, 145 / mm, 260 / mm, 40 / mm, 40 / mm );
	}elsif ($id_sucursal eq 10){
		$photo->image( $photo_file, 140 / mm, 270 / mm, 50 / mm, 21 / mm );
	 }else{
		$photo->image( $photo_file, 125 / mm, 270 / mm, 50 / mm, 18 / mm );
    }
    # FIN Si se quiere el LOGO descomentar esta seccion

    my $curr_start_y  = 0;
    my $pages_spanned = 0;
    my $curr_page    = $page; 
    
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Tabla Encabezado  <br>');                         

    # build the table layout
    ($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado,
         x => 50,
         -w => 495,
         start_y => 750, #795
         next_y  => 750,
         -start_h => 100,
         next_h  => 100,
         # some optional params
         -padding => 3,
         padding_right => 10,
		 # Con white no se ven las lineas
		 border_color => 'white',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => "#FFFFFF",
             font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
             font_size  => 14,
             #font_color => "#006600",
             repeat     => 1,
         },
         column_props => [
            {
                min_w => 70,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 200,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                #min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
            {
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],
#           # etc.
         ],
    );

   $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Fin Encabezado <br>');                         

  return ($curr_page, $num_page + 1, $curr_start_y);

}    
 
sub   pdfPrintZoneOP5Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 		= shift; 
       my $start_y  	= shift;
       my $next_start_y 	= shift; 
	   my $head_bg_color	= shift; 
	   
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> Inicio  <br>');                         
	   my $font_size     = 8; 
	 
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 

	 if ( $start_y <= 60 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
     
	 }

	 my $start_h = (646 - ( 676 - $start_y)); 
 
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> start_y  ' 		. $start_y 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> start_h  ' 		. $start_h 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> next_start_y  ' 	. $next_start_y . ' <br>');                         
     
	my $header_font = ""; 
	if ( $head_bg_color eq "#CCCCCC" ) {
		$header_font = "Arial Bold";


		(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
			 # required params
			 $pdf,
			 $page,
			 $texto,
			 x => 50,
			 -w => 495,
			 start_y => $start_y,
			 next_y  => $next_start_y,
			 ##-start_h => 400,
			 # 676 Es la posicion de Inicio de Todas las Paginas
			 # 616 es todo lo que quiero imprimir en cada pagina
			 -start_h => $start_h, #616 - ( 676 - $start_y),
			 #-start_h => 500,
			 next_h   => 500,
			 # some optional params
			 -padding => 2,
			 padding_right => 10,
			 font_size => $font_size, 
			 padding_top => 1, 
			 padding_bottom => 1, 
			 draw_border => 'vline', # tline, hline, vline, bline, all, none
			 # background_color_odd  => 'lightblue',
			 # background_color_even => "#CCCCCC", #cell background color for even rows
			 new_page_func => \&my_new_page_func,
			 header_props          => { 
				 bg_color    => $head_bg_color, ##CCCCCC #8CA6C5
				 font        => $pdf->corefont($header_font , -encoding => "latin1"),
				 font_size   => $font_size,
				 repeat      => 1,
				 draw_border => 'all',
			 },
			 column_props => [
				{
					min_w => 50,
					justify => "center",
					font => $pdf->corefont("Arial", -encoding => "latin1"),
					font_size => $font_size,
					#font_color=> 'white',
					#background_color => '#8CA6C5',
				},
				{
					min_w => 120,
					justify => "left",
					font => $pdf->corefont("Arial", -encoding => "latin1"),
					font_size => $font_size,
					#font_color=> 'white',
					#background_color => '#8CA6C5',
				},
				{
					min_w => 80,
					justify 	=> "right",
					font => $pdf->corefont("Arial", -encoding => "latin1"),
					font_size => $font_size,
				},
				
			 ],
			 cell_props => [
			   [#This is the first(header) row of the table and here wins header_props
			   ],
			   [#Row 2 
			   ],
			   [#Row 3
			   ],
			  
			 ],
		);
		$Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> Fin <br>');                         

		return ($end_page, $table_bot_y, $pages_spanned);
	} else { 
		$header_font = "Arial";

			(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
				 # required params
				 $pdf,
				 $page,
				 $texto,
				 x => 50,
				 -w => 495,
				 start_y => $start_y,
				 next_y  => $next_start_y,
				 ##-start_h => 400,
				 # 676 Es la posicion de Inicio de Todas las Paginas
				 # 616 es todo lo que quiero imprimir en cada pagina
				 -start_h => $start_h, #616 - ( 676 - $start_y),
				 #-start_h => 500,
				 next_h   => 500,
				 # some optional params
				 -padding => 2,
				 padding_right => 10,
				 font_size => $font_size, 
				 padding_top => 1, 
				 padding_bottom => 1, 
				 draw_border => 'vline', # tline, hline, vline, bline, all
				 # background_color_odd  => 'lightblue',
				 # background_color_even => "#CCCCCC", #cell background color for even rows
		#         header_props          => { 
		#             bg_color   => $head_bg_color, ##CCCCCC #8CA6C5
		#             font       => $pdf->corefont($header_font , -encoding => "latin1"),
		#             font_size  => 10,
		#             repeat     => 1,
		#         },
				 column_props => [
					{
						min_w => 50,
						justify => "center",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 120,
						justify => "left",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 80,
						justify 	=> "right",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
					},
					
				 ],
				 cell_props => [
				   [#This is the first(header) row of the table and here wins header_props
				   ],
				   [#Row 2 
				   ],
				   [#Row 3
				   ],
				 ],
			);		

			$Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> Fin <br>');                         

			return ($end_page, $table_bot_y, $pages_spanned);	
	}

}    

sub   pdfPrintZoneOP4Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 		= shift; 
       my $start_y  	= shift;
       my $next_start_y  = shift;
 	   my $head_bg_color = shift;   
	  
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> Inicio  <br>');                         
	my $font_size = 8 ; 
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 

	 if ( $start_y <= 30 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
     }

	 my $start_h = (646 - ( 676 - $start_y)); 
 
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> start_y  ' 		. $start_y 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> start_h  ' 		. $start_h 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> next_start_y  ' 	. $next_start_y . ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> texto  ' 			. $texto 		. ' <br>');                         
     
	my $header_font = "";  
	if ( $head_bg_color eq "#CCCCCC" ) {
		$header_font = "Arial Bold";
	} else { 
		$header_font = "Arial";
	}


	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
         -start_h => $start_h, #616 - ( 676 - $start_y),
		 #-start_h => 500,
         next_h   => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => "vline",
		 # background_color_odd  =>$head_bg_color, 
         # background_color_even => $head_bg_color,  #cell background color for even rows
         header_props          => { 
             bg_color    => $head_bg_color, ##CCCCCC #8CA6C5
             font        => $pdf->corefont($header_font , -encoding => "latin1"),
             font_size   => $font_size,
             repeat      => 1,
             draw_border => "all",
         },
         column_props => [
            {
                min_w => 110,
                justify => "center",
                font => $pdf->corefont('Arial' , -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
			},
            {
                min_w => 135,
                justify => "center",
                font => $pdf->corefont('Arial' , -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 135,
                justify => "center",
                font => $pdf->corefont('Arial'  , -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 110,
                justify 	=> "right",
                font => $pdf->corefont('Arial'  , -encoding => "latin1"),
                font_size => $font_size,
			}
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],
         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    

sub   pdfPrintZoneOP3Col {
       my $pdftable 		= shift;
       my $pdf      		= shift;
       my $page     		= shift;
       my $texto 			= shift; 
       my $start_y  		= shift;
       my $next_start_y		= shift; 
       my $head_bg_color	= shift; 
	   my $font_size		= shift;
	   my $draw_border		= shift;

	my $header_font = "";  
	if ( $head_bg_color eq "#CCCCCC" ) {
		$header_font = "Arial Bold";
	} else { 
		$header_font = "Arial";
	}

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP3Col -> Inicio <br>');                         
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	 # FGBM
	 if ( $start_y <= 30 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
     }
#fgbm
	 #	 my $start_h = (646 - ( 676 - $start_y)); 
 

 (my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
		 -start_h => 700 - ( 750 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => $draw_border, # tline, hline, vline, bline, all, none
         header_props          => { 
             bg_color    => $head_bg_color, ##CCCCCC #8CA6C5
             font        => $pdf->corefont($header_font , -encoding => "latin1"),
             font_size   => $font_size,
             repeat      => 1,
             draw_border => "all",
         },
         column_props => [
            {
                justify => "center",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
            {
                justify => "center",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
            },
            {
                justify => "right",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			}
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],
#           # etc.
         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP3Col -> Fin <br>');                         
	return ($end_page, $table_bot_y, $pages_spanned);

}    

sub   pdfPrintZoneOP2Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 	    = shift; 
       my $start_y  	= shift;
       my $next_start_y = shift;    
       my $bg_color     = shift;   

	   
	my $font_size = 8; 
	
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP2Col -> Inicio <br>');                         
	if ( $start_y <= 30 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
    }
	#	 my $start_h = (646 - ( 676 - $start_y)); 
	my $header_font = ""; 
	if ( $bg_color eq  "#CCCCCC" ){ 
		$header_font = "Arial Bold"; 
	} else {
		$header_font = "Arial"; 
	}
	

	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
		 #         -start_h => $start_h, #616 - ( 676 - $start_y),
		 -start_h => 700 - (750 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => 'vline',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => $bg_color, ##CCCCCC",
             font       => $pdf->corefont($header_font , -encoding => "latin1"),
             font_size  => $font_size,
             #font_color => "#006600",
             repeat     => 1,
			 draw_border => 'all',
         },
         column_props => [
            {
                #min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
			},
			{
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
          

         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP2Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    


sub   pdfPrintZoneOP1Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 	    = shift; 
       my $start_y  	= shift;
       my $next_start_y = shift;    
       my $bg_color     = shift;   

	   
	my $font_size = 8; 
	
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP1Col -> Inicio <br>');                         
	if ( $start_y <= 30 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
    }
	#	 my $start_h = (646 - ( 676 - $start_y)); 
	my $header_font = ""; 
	if ( $bg_color eq  "#CCCCCC" ){ 
		$header_font = "Arial Bold"; 
	} else {
		$header_font = "Arial"; 
	}
	
	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
		 #         -start_h => $start_h, #616 - ( 676 - $start_y),
		 -start_h => 700 - ( 750 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => 'vline',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => $bg_color, ##CCCCCC",
             font       => $pdf->corefont($header_font , -encoding => "latin1"),
             font_size  => $font_size,
             font_color => "#000000",
             repeat     => 1,
			 draw_border => 'all',
         },
         column_props => [
            {
                #min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
			},
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],

         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP1Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    

sub   pdfPrintZoneRET1Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 	    = shift; 
       my $start_y  	= shift;
       my $next_start_y = shift;  
       my $logo         = shift;  

	my $font_size = 8; 
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneRET1Col -> Inicio <br>');                         

	# Siempre una pagina nueva
	$start_y = $next_start_y;
    $page    =  $pdf->page();

     # Si se quiere el LOGO descomentar esta seccion
     my $photo = $page->gfx;
     my $photo_file = $pdf->image_gif($logo);
     $photo->image( $photo_file, 125 / mm, 270 / mm, 50 / mm, 18 / mm );
     # FIN Si se quiere el LOGO descomentar esta seccion

	
	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
		 -start_h => 500,
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => 'none',
         column_props => [
            {
                #min_w => 150,
                justify   => "left",
                font      => $pdf->corefont("Courier", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
			},
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneRET1Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    


sub generoPDFOP () {
	my $object  	= shift;

	# Inicializo PDF 
	my $pdftable = new PDF::Table;
	my $directorio = $Std::Config::DirImpresionesOPS;
	if ( $object->getProperty('id_sucursal') eq 10)
		{ $directorio = $Std::Config::DirImpresionesOPS_ush  }											
	my $archivo    = $directorio . "/OPF_" . $object->getProperty('N_COMP') . ".pdf";
 
	$pdf = new PDF::API2(-file => $archivo);
	my $page = $pdf->page();
	$pdf->mediabox('A4');
	# A4 as defined by PDF::API2 is h=842 w=545 for portrait
	if ($object->getProperty('id_sucursal') eq '7'){
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoNAV.gif';
	}elsif ($object->getProperty('id_sucursal') eq '10'){
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logocruising.gif';
	}else{
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logo_isa_1020x1020.gif';
	}
    $Std::Config::debugging_digikol->ShowOnDebug('LOGO:  ' . $logo . ' <br>');                         



	my $curr_page     		= $page;
	my $prev_page     		= $page;
	my $curr_start_y  		= 0;
	my $curr_head_y  		= 0;
	my $curr_page_num 		= 1;
	my $page_spawned 		= 1;
    my $next_page_start_y 	= 750; #$curr_start_y ;
    my $next_page_start_y2 	= 661; #$curr_start_y ;

	
	# ==================================================================================
	# ZONA : ENCABEZADO DEL PAGO
	# ==================================================================================

	$Std::Config::debugging_digikol->ShowOnDebug('Despues pdfPrintEncabezadoOP -> COD_COMP ' 
					. $object->getProperty('COD_COMP').  '<br>' );
	$Std::Config::debugging_digikol->ShowOnDebug('Despues pdfPrintEncabezadoOP -> N_COMP ' 
					. $object->getProperty('N_COMP').  '<br>' );
					
   	my $obj_fecha = Std::Fecha->new($object->getProperty('FECHA_EMIS'), 'DB');

	$$encabezado[0] = ['', '    ORDEN DE PAGO  (FONDOS)    ', '', ''];
    $$encabezado[1] = ['N° Orden de Pago:'
	                 , $object->getProperty('COD_COMP') . " " . $object->getProperty('N_COMP')
					 , 'Fecha: '
					 , $obj_fecha->getFecha() ];
	$$encabezado[2] = [''
	                 , ''
					 , 'Hoja: '
					 , $curr_page_num];
		
	## GENERO LLAMADA A TABLA             
	(my $curr_page, my $curr_page_num, my $curr_start_y) =  
	                                    pdfPrintEncabezadoOP($pdftable
										                   , $pdf
														   , $curr_page
														   , $encabezado
														   , $logo
	                                                       , $curr_page_num
														   , $object->getProperty('id_sucursal')
														   );

         
	 $Std::Config::debugging_digikol->ShowOnDebug('Despues pdfPrintEncabezadoOP -> Numero PAGINA ' . $curr_page_num.  '<br>' );
	 $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y:  ' . $curr_start_y . ' <br>');                         
    
	$curr_start_y = 661;
	
	# ==================================================================================
	# ZONA : IMPUTACION DEL PAGO
	# ==================================================================================
	my $bodyImputacion ; 
	my $total_linea_pag = 0; 
	my $linea			= 1;
	my $body_index		= 0;
	$$bodyImputacion [$body_index] = ['D/H', 'Descripción de la Cuenta', 'Importe']; 
	$body_index++; 
	$total_linea_pag++; 
	
	my $monto_total    	= 0.0; 
		
	## Detalle de los gastos hechos.
	$Std::Config::debugging_digikol->ShowOnDebug(' D/H antes del for:  ' . 
							  $object->getLineProperty('L_D_H',  $linea ) . 	' <br>');
	
	for (; ($linea <= $object->getMaxLine() and  $object->getLineProperty('L_D_H',  $linea) eq 'D' ); $linea++) 
	{
		
		$Std::Config::debugging_digikol->ShowOnDebug(' D/H :  ' . 
							  $object->getLineProperty('L_D_H',  $linea ) . 	' <br>');
		   
		### 03/07/2014
		## Formateo el nro para que tenga separadores de miles
		my $numero = Number::Format->new(	-thousands_sep   => '.',
													-decimal_point   => ',',
													-decimal_fill	 => 1,
													-decimal_digits => 2);
		my $importe_linea_fmt	= $numero->format_number($object->getLineProperty('L_MONTO',  $linea ));
		$monto_total			= $monto_total + $object->getLineProperty('L_MONTO',  $linea );
			
		$$bodyImputacion [$body_index] = [ $object->getLineProperty('L_D_H',  $linea ) 
										, $object->getLineProperty('L_COD_CTA',  $linea ) . ' - ' . 
												$object->getLineProperty('L_desc_cuenta',  $linea ) 
										, $importe_linea_fmt
										 ];

		# Agrego linea a linea para controlar el salto de pagina.
		# INICIO MMQT 13-AGO-04
		my $header_bg_color = ""; 
		if ( $body_index > 0 ){
			$header_bg_color = "#CCCCCC"; 		
		} else {
			$header_bg_color = "#FFFFFF"; 		
		}

		($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP5Col( $pdftable
																		, $pdf
																		, $curr_page
																		, $bodyImputacion
																		, $curr_start_y
																		, $next_page_start_y2 
																		, $header_bg_color # header bg_color  "#FFFFFF" o "#CCCCCC"
																		);
				## Valido si me pase una pagina
				$bodyImputacion = [];
				$body_index     = 0; 
				$total_linea_pag++; 

				if ($curr_start_y <= 60) {
					$total_linea_pag = 0; 
					# Agrego la linea de encabezado
					$$bodyImputacion [$body_index] = [ 'D/H'
												, 'Descripción de la Cuenta'
												, 'Importe' ]; 
					$total_linea_pag++; 
					$body_index++; 
				}
				if ($prev_page != $curr_page) {
			
					$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - cambio de página. <br>');                         
				


					$$encabezado[0] = ['', '      ORDEN DE PAGO  (FONDOS)   ', '', ''];
					$$encabezado[1] = ['N° Orden de Pago:'
									, $object->getProperty('COD_COMP') . " " . $object->getProperty('N_COMP')
									, 'Fecha: '
									, $obj_fecha->getFecha() ];
					$$encabezado[2] = [''
									, ''
									, 'Hoja: '
									, $curr_page_num];
							
					## GENERO LLAMADA A TABLA             
					(my $curr_page, $curr_page_num, my $curr_start_y) = 
											pdfPrintEncabezadoOP($pdftable
															, $pdf
															, $curr_page
															, $encabezado
															, $logo
															, $curr_page_num
															, $object->getProperty('id_sucursal'));
					$Std::Config::debugging_digikol->ShowOnDebug('Despues pdfPrintEncabezadoOP -> Numero PAGINA ' . $curr_page_num.  '<br>' );

					$prev_page   = $curr_page; 

			}
		 
		# FIN MMQT 13-AGO-04
		} ## Fin de comprobantes imputados
	
	my $indice_comp = $linea;		
		
	# Lineas en blanco
	$linea = $total_linea_pag; 
	$body_index = 0; 

	while ( $body_index <= 32 - $linea)
	{
		$$bodyImputacion [$body_index] = [ '' 
								, ''
								, ''
								
								];
		$body_index ++;

	}

	# ==================================================================================
	# SUB-ZONA : TOTALES DE LA IMPUTACION DEL PAGO
	# ==================================================================================	
	$$bodyImputacion [$body_index] = [ '' 
								, 'PAGO A CUENTA:'
								, ''];   


	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP5Col( $pdftable
																	, $pdf
																	, $curr_page
																	, $bodyImputacion
																	, $curr_start_y
																	, $next_page_start_y2 
																	,   "#FFFFFF" 
																	);

	$Std::Config::debugging_digikol->ShowOnDebug(' despues del pago a cuenta  <br>');	



	# ==================================================================================
	# SUB-ZONA : TOTALES DE LA IMPUTACION DEL PAGO
	# ==================================================================================	
	$body_index =0;
	my $numero = Number::Format->new(	-thousands_sep   => '.',
													-decimal_point   => ',',
													-decimal_fill	 => 1,
													-decimal_digits => 2);
	my $monto_total_fmt	= $numero->format_number($monto_total);
	$$bodyImputacion [$body_index] = [ '' 
								, 'TOTALES:'
								, $monto_total_fmt];   

	# Agrego linea a linea para controlar el salto de pagina.
	# INICIO MMQT 13-AGO-04
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP5Col( $pdftable
																	, $pdf
																	, $curr_page
																	, $bodyImputacion
																	, $curr_start_y
																	, $next_page_start_y2 
																	,   "#FFFFFF" 
																	);


													
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y3:  ' . $curr_start_y . ' <br>');                         

	$curr_start_y = $curr_start_y - 5; 
	
	# ==================================================================================
	# ZONA : DELLATE DE LOS COMPROBANTES PAGADOS
	# ==================================================================================
	my $bodyDetallePago ; 
    $bodyDetallePago = [];
	my $total_importe_h	= 0.00;
	$linea = 0; 
	$$bodyDetallePago [$linea] = ['D/H ', 'IMPUTACION CUENTA PRINCIPAL', 'IMPORTE' ]; 
	$linea ++;
   
	my $flag = 0;
	my $montoGanancias = 0.0;
	$Std::Config::debugging_digikol->ShowOnDebug(' D/H antes del for del haber:  ' . 
							  $object->getLineProperty('L_D_H',  $indice_comp ) . 	' <br>');
	# Agrega las lineas de retenciones IGUAL a Ganancias , si existe sino va una linea vacia
	for ( my $i = $indice_comp; $i <= $object->getMaxLine() and $object->getLineProperty('L_D_H',  $i) eq 'H'; $i++) {
		        
		my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ',',
											-decimal_fill	 => 1,
											-decimal_digits => 2);
		my $importe_fmt	= $numero->format_number($object->getLineProperty('L_MONTO',  $i));
		$total_importe_h = $total_importe_h + $object->getLineProperty('L_MONTO',  $i);
		$$bodyDetallePago [$linea] = [ $object->getLineProperty('L_D_H',  $i)
									,  $object->getLineProperty('L_COD_CTA',  $i ) . ' - ' . 
										 $object->getLineProperty('L_desc_cuenta',  $i ) 
									,  $importe_fmt ]; 
		$linea ++;			
	} ## Terminan cuentas del haber
	
	while ( $linea <=6 ) {
   
		$$bodyDetallePago [$linea] = ['', '', '']; 
		$linea ++;
	}  

	my $numero = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ',',
										-decimal_fill	 => 1,
										-decimal_digits => 2);
	my $total_importe_h_fmt	= $numero->format_number($total_importe_h);	
	$$bodyDetallePago [$linea] = ['', 'TOTALES      :', $total_importe_h_fmt]; 
	$linea ++;

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y4:  ' . $curr_start_y . ' <br>');                         

	# =========================================================================
	# INICIO MMQT 13-AGO-04	
	# VALIDO SI EL GRUPO ENTRA EN LA PAGINA CORRIENTE
	# =========================================================================
	if ( $curr_start_y <= 180 ) {
		$curr_start_y 	= $next_page_start_y2;
		$curr_page   	=  $pdf->page();

		$$encabezado[2] = [''
	                 , ''
					 , 'Hoja: '
					 , $curr_page_num];
							
		## GENERO LLAMADA A TABLA             
		(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));
		$prev_page 		= $curr_page; 
    }
	# =========================================================================
	# FIN MMQT 13-AGO-04
	# =========================================================================

	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP3Col($pdftable
													 , $pdf
													 , $curr_page
													 , $bodyDetallePago
	                                                 , $curr_start_y
													 , $next_page_start_y2
													 , "#CCCCCC"
													 , 8
													 , "vline");

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5:  ' . $curr_start_y . ' <br>');                         

	$curr_start_y = $curr_start_y - 5; 
	
	
	
    ## Sección detalle Cheques
    my $bodyCheque ; 
    $bodyCheque = [];
	$linea = 0;
	$$bodyCheque [$linea] = ['Banco'
	                           , 'Chequera/Nro.Cheque'
							   , 'Fecha'
							   , 'Importe'
							   ]; 
	$linea ++;
    
    # Lista de Cheques
    # Comprobantes imputados.
    for ( my $i = 1; $i <= $object->getMaxLineFon(); $i++)
    {
	
		my $importe_cheque = 0.0; 
		$importe_cheque = $object->getLineProperty('LFON_IMPORTE_CH',  $i);
		
		
		### 03/07/2014
		## Formateo el nro para que tenga separadores de miles
		my $numero = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ',',
										-decimal_fill	 => 1,
										-decimal_digits => 2);
		my $importe_cheque_fmt	= $numero->format_number($importe_cheque);	
		
		$$bodyCheque [$linea] = [$object->getLineProperty('LFON_desc_banco',  $i)
	                           , $object->getLineProperty('LFON_CHEQUERA',  $i) . "-" . $object->getLineProperty('LFON_NRO_CHEQUE',  $i) 
							   , $object->getLineProperty('LFON_FECHA_CHEQUE',  $i) 
							   , $importe_cheque_fmt
							   ]; 
		$linea ++;
    }
    
    while ( $linea <=5 ) {
		$$bodyCheque [$linea] = ['', '', '' , '']; 
		$linea ++;
    }

	# =========================================================================
	# INICIO MMQT 13-AGO-04	
	# VALIDO SI EL GRUPO ENTRA EN LA PAGINA CORRIENTE
	# =========================================================================
	if ( $curr_start_y <= 70 ) {
		$curr_start_y 	= $next_page_start_y2;
		$curr_page   	=  $pdf->page();

		$$encabezado[2] = [''
	                 , ''
					 , 'Hoja: '
					 , $curr_page_num];
							
		## GENERO LLAMADA A TABLA             
		(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));
		$prev_page 		= $curr_page; 
    }
	# =========================================================================
	# FIN MMQT 13-AGO-04
	# =========================================================================

	## Add Tabla Imputacion
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5.1:  ' . $curr_start_y . ' <br>');                         
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP4Col($pdftable
	                                               , $pdf
												   , $curr_page
												   , $bodyCheque
												   , $curr_start_y
												   , $next_page_start_y2
												   ,  "#CCCCCC" 
												   );


    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5.2:  ' . $curr_start_y . ' <br>');                         
	$curr_start_y = $curr_start_y - 3; 

	# Inicio 2014-sep-25
	# Linea de observaciones
    $linea = 0; 
	my $bodyObs ; 	
	# $$bodyObs [$linea++] = ['Texto Primera Linea en la segunda hay 80 1234567890123456789012345678901234567890' 
	                      # . ' 1234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890'];
	$$bodyObs [$linea++] = ['Observaciones :   ' . $object->getProperty('OBSERVACIONES')];
	                      
	
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP1Col($pdftable
														 , $pdf
														 , $curr_page
														 , $bodyObs
														 , $curr_start_y
														 , $next_page_start_y2
														 , "#FFFFFF");

	$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5:  ' . $curr_start_y . ' <br>');
	$curr_start_y = $curr_start_y - 3; 
	# Fin 2014-sep-25
	
	
	
	## Sección detalle Cotizacion
    my $bodyCotizacion ; 
	$linea = 0;
	### 03/07/2014
	## Formateo el nro para que tenga separadores de miles
	my $numero = Number::Format->new(	-thousands_sep   => '.',
									-decimal_point   => ','	,
									-decimal_fill	 => 1,
									-decimal_digits => 3);
	my $cotizacion_fmt	= $numero->format_number($object->getProperty('COTIZACION'));
	$$bodyCotizacion [$linea] = ['COTIZACION'
	                           , $cotizacion_fmt
							   ]; 
	$linea ++;
	## Add Tabla Imputacion
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y6:  ' . $curr_start_y . ' <br>');                         

	# =========================================================================
	# INICIO MMQT 13-AGO-04	
	# VALIDO SI EL GRUPO ENTRA EN LA PAGINA CORRIENTE
	# =========================================================================
	if ( $curr_start_y <= 60 ) {
		$curr_start_y 	= $next_page_start_y2;
		$curr_page   	=  $pdf->page();

		$$encabezado[2] = [''
	                 , ''
					 , 'Hoja: '
					 , $curr_page_num];
							
		## GENERO LLAMADA A TABLA             
		(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));
		$prev_page 		= $curr_page; 
    }
	# =========================================================================
	# FIN MMQT 13-AGO-04	
	# =========================================================================
	
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP2Col($pdftable, $pdf, $curr_page, $bodyCotizacion
	                                               , $curr_start_y, $next_page_start_y2
												   , "#FFFFFF");

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y7:  ' . $curr_start_y . ' <br>');                         

	$curr_start_y = $curr_start_y - 10; 
	

	## Sección detalle Cotizacion
    my $bodyFirmas ; 
	$linea = 0;
	$$bodyFirmas [$linea] = [' '
	                         ,' '
	                         ,' '
							  ]; 
	$linea ++;
	$$bodyFirmas [$linea] = ['     CONFECCIONO'
	                            ,'     APROBACION '
	                            ,'   FIRMA'
							    ]; 
	$linea ++;

	# =========================================================================
	# INICIO MMQT 13-AGO-04	
	# VALIDO SI EL GRUPO ENTRA EN LA PAGINA CORRIENTE
	# =========================================================================
	if ( $curr_start_y <= 60 ) {
		$curr_start_y 	= $next_page_start_y2;
		$curr_page   	=  $pdf->page();

			$$encabezado[2] = [''
	                 , ''
					 , 'Hoja: '
					 , $curr_page_num];
							
		## GENERO LLAMADA A TABLA             
		(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));
		$prev_page 		= $curr_page; 
    }
	# =========================================================================
	# FIN MMQT 13-AGO-04	
	# =========================================================================
		
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y8:  ' . $curr_start_y . ' <br>');                         
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP3Col(
															  $pdftable
															, $pdf
															, $curr_page
															, $bodyFirmas
															, $curr_start_y
															, $next_page_start_y2
															, "#FFFFFF"
															,10
															, "all" );

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y9:  ' . $curr_start_y . ' <br>');                         
    $Std::Config::debugging_digikol->ShowOnDebug('Grabo PDF: ' . $archivo .  ' <br>');
	
	$pdf->saveas();

	return $archivo;	
    
} # generoPDFOP




sub getCuentaCompras { 

  my $object  = shift;
  my $v_campo  = shift;
  my $tipo  = shift;
  
  #====================================================================================
  # Traigo codigos de iva
  #====================================================================================
  my $queryst="";
  $queryst.="SELECT cod_cta , descripcio ";
  $queryst.="FROM isa_plan_cuentas_tango ";
  if ( $tipo eq 'Ingresos Brutos')
    {$queryst.="WHERE cod_agrupa = 'IB' ";}
  else  
    {$queryst.="WHERE cod_agrupa = 'IV' ";}
  $Std::Config::debugging_digikol->ShowOnDebug('Cta compras :  -> ' . $queryst . "<br> ");

  my $queryperc    = Std::Query->new($object->{'CONEXION'});
  $queryperc->querymultiple($queryst);
  my $arregloperc    = $queryperc->getfilas();
  my $cantperc       = $queryperc->getcantfilas();

  my $combotipo= Std::ComboOpciones->new($v_campo);

  $combotipo->addopcion( '','' );
    for (my $x_perc=0; $x_perc<$cantperc; $x_perc++)
   {
    $combotipo->addopcion($arregloperc->[$x_perc]{'cod_cta'},$arregloperc->[$x_perc]{'descripcio'} );
   }

  return $combotipo;
}  
    

sub getBotonera() {
  my $object       	= shift;
  my $tipo      	= shift;

  my $txt_botonera  = "";
  my $id_imagen     = "";
  
 ### Seteo imagen para el boton Imprimir Proforma
 my $tagimgimprimirOpf	= Std::HTMLObject->new();
 $tagimgimprimirOpf->setproperty('tipo','img');
 $tagimgimprimirOpf->setproperty('name','img_imprimiropf');
 $tagimgimprimirOpf->setproperty('alt','Imprimir la OPF');

 ### Seteo imagen para el boton Imprimir Proforma Inhabilitado
 my $tagimgimprimirOpfinhab	= Std::HTMLObject->new();
 $tagimgimprimirOpfinhab->setproperty('tipo','img');
 $tagimgimprimirOpfinhab->setproperty('name','img_imprimiropfinahb');
 $tagimgimprimirOpfinhab->setproperty('alt','No se puede imprimir la OPF');


  my $atributos=undef;
  if ($tipo eq "GRANDE")
    {
      $atributos->{'height'}='25';
      $atributos->{'border'}='0';
      $tagimgimprimirOpf->setproperty('src',$Std::Theme::botonimprimirproformagde);
	  $tagimgimprimirOpfinhab->setproperty('src',$Std::Theme::botonimprimirproformagdeinhab);
    }
  else
    {
      $atributos->{'height'}='25';
      $atributos->{'border'}='0';
      $tagimgimprimirOpf->setproperty('src',$Std::Theme::botonimprimirproforma);
	  $tagimgimprimirOpfinhab->setproperty('src',$Std::Theme::botonimprimirproformainhab);
    }

  $tagimgimprimirOpf->setproperty('atributos',$atributos);
  $tagimgimprimirOpfinhab->setproperty('atributos',$atributos);

  $txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
  $txt_botonera.="  <tr>\n";

  # Armo celda de Visualizacion
  my $linktag = Std::HTMLObject->new();
  $linktag->setproperty('tipo', 'link');
  $linktag->setproperty('name', 'linkprint');
  $linktag->setproperty('href', $Pag::Config::cgiimpresion_opfs . "?action=imprimir&cod_comp=" 
									. $object->getProperty('COD_COMP') . "&n_comp=" 
									. $object->getProperty('N_COMP')."&id_sucursal=".$object->getProperty('id_sucursal'));
  $linktag->setproperty('content',$tagimgimprimirOpf->gethtml());
  my $atributos=undef;
  $atributos->{'target'}='_blank';
  $linktag->setproperty('atributos',$atributos);

  my $tag = Std::HTMLObject->new();
  $tag->setproperty('tipo','celda');
  $tag->setproperty('name','imprimir');
  $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
  $tag->setproperty('content',$linktag->gethtml());
  my $atributos=undef;
  $tag->setproperty('atributos',$atributos);
  $txt_botonera.=$tag->gethtml();
  

  $txt_botonera.="  </tr>\n";
  $txt_botonera.="</table>\n";

  return $txt_botonera;
}

sub equal {
    my ($A, $B, $dp) = @_;

    return sprintf("%.${dp}g", $A) eq sprintf("%.${dp}g", $B);
}

sub getFormaDePago () {

  my $object    = shift;
    
  my $queryst="";
  my $query      = Std::Query->new( $object->{'CONEXION'} );
  my $result = "";

  $queryst.=" SELECT ctas.COD_CTA, cast(ctas.COD_CTA as varchar) as cuenta_cast "; 
  $queryst.="      , ctas.DESCRIPCIO "; 
  $queryst.="      , ctas.MONEDA_EX  MONEDA"; 
  $queryst.="      , CASE WHEN ctas.MONEDA_EX = 1 THEN 'DOLARES' WHEN ctas.MONEDA_EX = 0 THEN 'PESOS' END MONEDA_CTA ";
  $queryst.=" FROM isa_tesoreria_cuentas ctas ";
  $queryst.=" WHERE ctas.FONDO = 1 ";
  $Std::Config::debugging_digikol->ShowOnDebug('Cuentas Bancarias --> : ' . $queryst . " --- "  . '<br>');
  $query->querymultiple($queryst);
  my $arregloretenciones  = $query->getfilas();       
  my $cantretenciones    = $query->getcantfilas();
  
  return ($arregloretenciones, $cantretenciones) ;

}

1;
